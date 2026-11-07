/* @ds-bundle: {"format":4,"namespace":"DanielRE","components":[{"name":"Button"},{"name":"StatusChip"},{"name":"SectionHeader"},{"name":"AuctionCard"},{"name":"TermsTable"},{"name":"InquiryForm"},{"name":"SiteHeader"}]} */
(function () {
  var React = window.React;
  var h = React.createElement;
  function cx() { return Array.prototype.slice.call(arguments).filter(Boolean).join(' '); }

  function Button(p) {
    var variant = p.variant || 'primary';
    var cls = cx('dre-btn', 'dre-btn--' + variant, p.size === 'sm' && 'dre-btn--sm', p.disabled && 'dre-btn--disabled', p.className);
    if (p.href) return h('a', { className: cls, href: p.href, 'aria-disabled': p.disabled || undefined }, p.children);
    return h('button', { className: cls, type: p.type || 'button', disabled: p.disabled, onClick: p.onClick }, p.children);
  }

  var STATUS = { upcoming: 'Upcoming', live: 'Live', contract: 'Under contract', sold: 'Sold', withdrawn: 'Withdrawn' };
  function StatusChip(p) {
    var s = p.status || 'upcoming';
    return h('span', { className: cx('dre-chip', 'dre-chip--' + s, p.className) }, p.children || STATUS[s] || s);
  }

  function SectionHeader(p) {
    var size = p.size || 'lg';
    var Tag = p.as || (size === 'xl' ? 'h1' : size === 'lg' ? 'h1' : 'h2');
    return h('header', { className: cx('dre-sh', p.className) },
      p.eyebrow ? h('p', { className: cx('dre-sh__eyebrow', p.eyebrowTone === 'brass' && 'dre-sh__eyebrow--brass') }, p.eyebrow) : null,
      h(Tag, { className: cx('dre-sh__title', 'dre-sh__title--' + size) }, p.title),
      p.lead ? h('p', { className: 'dre-sh__lead' }, p.lead) : null
    );
  }

  function AuctionCard(p) {
    var status = p.status || 'upcoming';
    var dateLine = status === 'sold' ? ('Sold ' + (p.soldDate || '')) : (p.date ? 'Auction ' + p.date : null);
    return h('article', { className: cx('dre-card', p.className) },
      h('div', { className: 'dre-card__media' },
        p.image ? h('img', { src: p.image, alt: p.imageAlt || '' }) : null,
        h(StatusChip, { status: status })
      ),
      h('div', { className: 'dre-card__body' },
        p.eyebrow ? h('div', { className: 'dre-card__eyebrow' }, p.eyebrow) : null,
        h('h3', { className: 'dre-card__title' }, p.href ? h('a', { href: p.href, style: { color: 'inherit', textDecoration: 'none' } }, p.title) : p.title),
        p.meta ? h('p', { className: 'dre-card__meta' }, p.meta) : null,
        dateLine ? h('p', { className: cx('dre-card__date', status === 'sold' && 'dre-card__date--sold') }, dateLine) : null,
        p.terms ? h('p', { className: 'dre-card__terms' }, p.terms) : null,
        (p.primaryAction || p.secondaryAction) ? h('div', { className: 'dre-card__actions' },
          p.primaryAction ? h(Button, { variant: p.primaryAction.variant || 'brass', size: 'sm', href: p.primaryAction.href, onClick: p.primaryAction.onClick }, p.primaryAction.label) : null,
          p.secondaryAction ? h(Button, { variant: 'quiet', size: 'sm', href: p.secondaryAction.href, onClick: p.secondaryAction.onClick }, p.secondaryAction.label) : null
        ) : null
      )
    );
  }

  function TermsTable(p) {
    var rows = (p.rows || []).filter(function (r) { return r && r.value != null && r.value !== ''; });
    return h('div', null,
      h('table', { className: cx('dre-terms', p.className) },
        p.caption ? h('caption', null, p.caption) : null,
        h('tbody', null, rows.map(function (r, i) {
          return h('tr', { key: i, className: r.deadline ? 'dre-terms__deadline' : undefined },
            h('th', { scope: 'row' }, r.label),
            h('td', null, r.value, r.note ? h('small', null, r.note) : null)
          );
        }))
      ),
      p.note ? h('p', { className: 'dre-terms__note' }, p.note) : null
    );
  }

  var ROLES = ['Buyer / investor', 'Property owner', 'Attorney', 'CPA / fiduciary', 'Bank / lender', 'Broker', 'Nonprofit'];
  function InquiryForm(p) {
    var st = React.useState({ sent: false, errors: {} });
    var state = st[0], setState = st[1];
    function submit(e) {
      e.preventDefault();
      var f = e.target;
      var errors = {};
      if (!f.name.value.trim()) errors.name = 'Enter your name.';
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.value)) errors.email = 'Enter a valid email.';
      if (Object.keys(errors).length) { setState({ sent: false, errors: errors }); return; }
      if (p.onSubmit) p.onSubmit({ name: f.name.value, email: f.email.value, phone: f.phone.value, role: f.role.value, message: f.message.value });
      setState({ sent: true, errors: {} });
    }
    if (state.sent) return h('div', { className: 'dre-form' }, h('p', { className: 'dre-form__success' }, p.successText || 'Received. We reply within one business day.'));
    function field(name, label, type, extra) {
      var err = state.errors[name];
      return h('div', { className: cx('dre-field', err && 'dre-field--error') },
        h('label', { htmlFor: 'dre-' + name }, label),
        type === 'select'
          ? h('select', { id: 'dre-' + name, name: name, defaultValue: p.defaultRole || '' }, h('option', { value: '' }, 'Select one'), (p.roles || ROLES).map(function (r) { return h('option', { key: r, value: r }, r); }))
          : type === 'textarea'
            ? h('textarea', { id: 'dre-' + name, name: name, rows: 4, placeholder: extra })
            : h('input', { id: 'dre-' + name, name: name, type: type, placeholder: extra, autoComplete: name === 'phone' ? 'tel' : name }),
        err ? h('div', { className: 'dre-field__error' }, err) : null
      );
    }
    return h('form', { className: cx('dre-form', p.className), onSubmit: submit, noValidate: true },
      p.title ? h('h3', { className: 'dre-form__title' }, p.title) : null,
      h('div', { className: 'dre-form__row dre-form__row--2' }, field('name', 'Name', 'text'), field('email', 'Email', 'email')),
      h('div', { className: 'dre-form__row dre-form__row--2' }, field('phone', 'Phone', 'tel'), field('role', 'I am a', 'select')),
      field('message', p.messageLabel || 'What can we help with?', 'textarea', p.messagePlaceholder || ''),
      h('div', null, h(Button, { variant: p.buttonVariant || 'primary', type: 'submit' }, p.buttonLabel || 'Send inquiry')),
      h('p', { className: 'dre-form__consent' }, p.consentText || 'By submitting you agree to receive auction and property updates by email and SMS. Unsubscribe any time.')
    );
  }

  var DOORS = [{ key: 'brokerage', label: 'Brokerage', href: '/' }, { key: 'auctions', label: 'Auctions', href: '/auctions' }, { key: 'benefit', label: 'Benefit auctions', href: '/benefit-auctions' }];
  function SiteHeader(p) {
    var doors = p.doors || DOORS;
    return h('header', { className: cx('dre-header', p.className) },
      h('div', { className: 'dre-header__inner' },
        h('a', { className: 'dre-header__mark', href: p.homeHref || '/' }, h('b', null, 'Daniel Real Estate'), h('span', null, 'Real Estate · Auctions')),
        h('nav', { className: 'dre-header__doors', 'aria-label': 'Primary' }, doors.map(function (d) {
          return h('a', { key: d.key, href: d.href, className: cx('dre-header__door', d.key === p.active && 'dre-header__door--active'), 'aria-current': d.key === p.active ? 'page' : undefined }, d.label);
        })),
        h('div', { className: 'dre-header__spacer' }),
        p.phone ? h('a', { className: 'dre-header__phone', href: 'tel:' + p.phone.replace(/[^\d+]/g, '') }, p.phone) : null,
        p.cta ? h(Button, { variant: p.cta.variant || 'primary', size: 'sm', href: p.cta.href }, p.cta.label) : null
      )
    );
  }

  window.DanielRE = { Button: Button, StatusChip: StatusChip, SectionHeader: SectionHeader, AuctionCard: AuctionCard, TermsTable: TermsTable, InquiryForm: InquiryForm, SiteHeader: SiteHeader };
})();
